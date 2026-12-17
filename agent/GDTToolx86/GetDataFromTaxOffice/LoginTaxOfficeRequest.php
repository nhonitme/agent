<?php

namespace App\Http\Requests\GetDataFromTaxOffice;


use Illuminate\Foundation\Http\FormRequest;
use App\Http\Requests\BaseRequest;
use Validator;
use stdClass;

class LoginTaxOfficeRequest extends BaseRequest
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
        if(empty($this->Username)){
            $_validator->errors()->add('Username', 'Username: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        if(empty($this->Password)){
            $_validator->errors()->add('Password', 'Password: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        return $_validator;
    }

    public function getData(){
        $result = new stdClass;
        $result->CompanyCD = $this->CompanyCD;
        $result->Username = $this->Username;
        $result->Password = $this->Password;
        $result->Token = "";
        return $result;
    }
}


