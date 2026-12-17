<?php

namespace App\Http\Requests\GetDataFromTaxOffice;


use Illuminate\Foundation\Http\FormRequest;
use App\Http\Requests\BaseRequest;
use Validator;
use stdClass;

class GetDetailTaxOfficeRequest extends BaseRequest
{
    /**
     * Get the validation rules that apply to the request.
     *
     * @return array
     */
    public function rules()
    {
        return [
            //
        ];
    }
    /**
     * [validation description]
     * @return [type] [description]
     */
    public function validation(){
        $_validator = Validator::make(array(),array());
        if(empty($this->CompanyCD)){
            $_validator->errors()->add('CompanyCD', 'CompanyCD: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        if(empty($this->nbmst)){
            $_validator->errors()->add('nbmst', 'nbmst: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        if(empty($this->khhdon)){
            $_validator->errors()->add('khhdon', 'khhdon: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        if(empty($this->shdon)){
            $_validator->errors()->add('shdon', 'shdon: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        if(empty($this->khmshdon)){
            $_validator->errors()->add('khmshdon', 'khmshdon: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        return $_validator;
    }

    public function getData(){
        $result = new stdClass;
        $result->CompanyCD = $this->CompanyCD;
        $result->nbmst = $this->nbmst;
        $result->khhdon = $this->khhdon;
        $result->shdon = $this->shdon;
        $result->khmshdon = $this->khmshdon;
        $result->DbName = isset($this->DbName)?$this->DbName:"";
        $result->type = isset($this->type)?$this->type:0;
        return $result;
    }
}


