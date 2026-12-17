<?php

namespace App\Http\Requests\GetDataFromTaxOffice;


use Illuminate\Foundation\Http\FormRequest;
use App\Http\Requests\BaseRequest;
use Validator;
use stdClass;

class GetHtmlTaxRequest extends BaseRequest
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
        if(empty($this->Mhdon)){
            $_validator->errors()->add('Mhdon', 'Mhdon: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        if(empty($this->DbName)){
            $_validator->errors()->add('DbName', 'DbName: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        return $_validator;
    }

    public function getData(){
        $result = new stdClass;
        $result->CompanyCD = $this->CompanyCD;
        $result->mhdon = $this->Mhdon;
        $result->nbmst = '';
        $result->khhdon = '';
        $result->shdon = '';
        $result->khmshdon = '';
        $result->type = isset($this->Type)?$this->Type:0; //0 bên mua, 1 bên bán 
        $result->DbName = isset($this->DbName)?$this->DbName:"";
        return $result;
    }
}


